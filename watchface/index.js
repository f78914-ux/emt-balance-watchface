/**
 * Rugged EMT-Paramedic Customizable Watchface for Amazfit Balance (480x480, Zepp OS 3.0+)
 *
 * Uses modern Zepp OS 3.0+ '@zos/ui' ES imports (with legacy hmUI fallback),
 * 4 independently customizable WATCHFACE_EDIT_GROUP zones, low-power 6 FPS IMG_ANIM
 * (3 cycles per wake, tap-to-replay, STOP on pause_call), and zero JS polling timers.
 */

import * as zosUI from '@zos/ui'

const ui = (zosUI && zosUI.createWidget) ? zosUI : (typeof hmUI !== 'undefined' ? hmUI : {})
const createWidget = ui.createWidget
const W = ui.widget || {}
const PROP = ui.prop || {}
const ALIGN = ui.align || {}
const EVENT = ui.event || {}
const DATA_TYPE = ui.data_type || {}
const EDIT_TYPE = ui.edit_type || {}
const SHOW_LEVEL = ui.show_level || {}
const ANIM_STATUS = ui.anim_status || { START: 1, PAUSE: 2, RESUME: 3, STOP: 4 }

const CUSTOM_TYPE_DIGITAL_TIME = 100001

const FONT_MD = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9'].map((d) => `fonts/md/${d}.png`)
const FONT_SM = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9'].map((d) => `fonts/sm/${d}.png`)
const WEEK_TC = ['0', '1', '2', '3', '4', '5', '6'].map((d) => `fonts/week_tc/${d}.png`)
const WEEK_SC = ['0', '1', '2', '3', '4', '5', '6'].map((d) => `fonts/week_sc/${d}.png`)
const WEEK_EN = ['0', '1', '2', '3', '4', '5', '6'].map((d) => `fonts/week_en/${d}.png`)
const RING_BAT = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10'].map((d) => `rings/bat_${d}.png`)
const RING_STEP = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10'].map((d) => `rings/step_${d}.png`)

const LOW_POWER_ANIM_FPS = 6
const LOW_POWER_REPEAT_COUNT = 3
const REST_FRAME_INDEX = 11

function safeCreate(widgetType, params) {
  try {
    if (!createWidget || widgetType === undefined) return null
    return createWidget(widgetType, params)
  } catch (e) {
    return null
  }
}

WatchFace({
  onInit() {
    this.animWidgets = []
  },

  build() {
    if (!this.animWidgets) this.animWidgets = []
    this.init_view()
  },

  onDestroy() {
    this.stopAllAnimations()
    this.animWidgets = []
  },

  createLowPowerAnim(opts) {
    const anim = safeCreate(W.IMG_ANIM, {
      x: opts.x,
      y: opts.y,
      anim_path: opts.anim_path,
      anim_prefix: opts.anim_prefix,
      anim_ext: 'png',
      anim_fps: opts.anim_fps || LOW_POWER_ANIM_FPS,
      anim_size: opts.anim_size || 12,
      repeat_count: LOW_POWER_REPEAT_COUNT,
      anim_repeat: false,
      anim_status: ANIM_STATUS.START,
      display_on_restart: true,
      default_frame_index: opts.default_frame_index !== undefined ? opts.default_frame_index : REST_FRAME_INDEX,
      show_level: SHOW_LEVEL.ONLY_NORMAL
    })

    if (anim) {
      try {
        anim.addEventListener(EVENT.CLICK_DOWN, () => {
          try {
            const running = anim.getProperty(PROP.ANIM_IS_RUNINNG)
            if (!running) {
              anim.setProperty(PROP.ANIM_STATUS, ANIM_STATUS.START)
            }
          } catch (e) {}
        })
      } catch (e) {}
      this.animWidgets.push(anim)
    }
    return anim
  },

  stopAllAnimations() {
    if (!this.animWidgets) return
    for (let i = 0; i < this.animWidgets.length; i++) {
      try {
        this.animWidgets[i].setProperty(PROP.ANIM_STATUS, ANIM_STATUS.STOP)
      } catch (e) {}
    }
  },

  startAllAnimations() {
    if (!this.animWidgets) return
    for (let i = 0; i < this.animWidgets.length; i++) {
      try {
        this.animWidgets[i].setProperty(PROP.ANIM_STATUS, ANIM_STATUS.START)
      } catch (e) {}
    }
  },

  /**
   * Render a rugged 124x124 circular sub-dial complication at top-left (gx, gy).
   */
  drawCircleComplication(gx, gy, editType, isBottomDualDefault) {
    const SHOW_NORMAL = SHOW_LEVEL.ONLY_NORMAL

    switch (editType) {
      case EDIT_TYPE.HEART: {
        safeCreate(W.IMG, {
          x: gx,
          y: gy,
          src: 'rings/hr_zone.png',
          show_level: SHOW_NORMAL
        })
        safeCreate(W.IMG, {
          x: gx + 49,
          y: gy + 15,
          src: 'icons/heart.png',
          show_level: SHOW_NORMAL
        })
        this.createLowPowerAnim({
          x: gx + 14,
          y: gy + 39,
          anim_path: 'anim/ecg',
          anim_prefix: 'ecg',
          anim_size: 12,
          default_frame_index: 11
        })
        safeCreate(W.TEXT_IMG, {
          x: gx + 16,
          y: gy + 73,
          w: 92,
          h: 26,
          type: DATA_TYPE.HEART,
          font_array: FONT_MD,
          h_space: 1,
          align_h: ALIGN.CENTER_H,
          show_level: SHOW_NORMAL
        })
        safeCreate(W.IMG, {
          x: gx + 36,
          y: gy + 98,
          src: 'icons/lbl_bpm.png',
          show_level: SHOW_NORMAL
        })
        break
      }

      case EDIT_TYPE.BATTERY: {
        safeCreate(W.IMG_LEVEL, {
          x: gx,
          y: gy,
          w: 124,
          h: 124,
          image_array: RING_BAT,
          image_length: RING_BAT.length,
          type: DATA_TYPE.BATTERY,
          show_level: SHOW_NORMAL
        })
        this.createLowPowerAnim({
          x: gx + 38,
          y: gy + 28,
          anim_path: 'anim/bat',
          anim_prefix: 'bat',
          anim_size: 12,
          default_frame_index: 11
        })
        safeCreate(W.TEXT_IMG, {
          x: gx + 14,
          y: gy + 61,
          w: 96,
          h: 26,
          type: DATA_TYPE.BATTERY,
          font_array: FONT_MD,
          unit_sc: 'fonts/md/pct.png',
          unit_tc: 'fonts/md/pct.png',
          unit_en: 'fonts/md/pct.png',
          h_space: 1,
          align_h: ALIGN.CENTER_H,
          show_level: SHOW_NORMAL
        })
        break
      }

      case EDIT_TYPE.STEP: {
        safeCreate(W.IMG_LEVEL, {
          x: gx,
          y: gy,
          w: 124,
          h: 124,
          image_array: RING_STEP,
          image_length: RING_STEP.length,
          type: DATA_TYPE.STEP,
          show_level: SHOW_NORMAL
        })

        if (isBottomDualDefault) {
          this.createLowPowerAnim({
            x: gx + 44,
            y: gy + 11,
            anim_path: 'anim/step',
            anim_prefix: 'step',
            anim_size: 12,
            default_frame_index: 0
          })
          safeCreate(W.TEXT_IMG, {
            x: gx + 14,
            y: gy + 42,
            w: 96,
            h: 20,
            type: DATA_TYPE.STEP,
            font_array: FONT_SM,
            h_space: 0,
            align_h: ALIGN.CENTER_H,
            show_level: SHOW_NORMAL
          })
          safeCreate(W.IMG, {
            x: gx + 47,
            y: gy + 63,
            src: 'icons/weather.png',
            show_level: SHOW_NORMAL
          })
          safeCreate(W.TEXT_IMG, {
            x: gx + 16,
            y: gy + 86,
            w: 92,
            h: 20,
            type: DATA_TYPE.WEATHER_CURRENT,
            font_array: FONT_SM,
            negative_image: 'fonts/sm/minus.png',
            unit_sc: 'fonts/sm/degc.png',
            unit_tc: 'fonts/sm/degc.png',
            unit_en: 'fonts/sm/degc.png',
            h_space: 0,
            align_h: ALIGN.CENTER_H,
            show_level: SHOW_NORMAL
          })
        } else {
          this.createLowPowerAnim({
            x: gx + 44,
            y: gy + 22,
            anim_path: 'anim/step',
            anim_prefix: 'step',
            anim_size: 12,
            default_frame_index: 0
          })
          safeCreate(W.TEXT_IMG, {
            x: gx + 12,
            y: gy + 60,
            w: 100,
            h: 20,
            type: DATA_TYPE.STEP,
            font_array: FONT_SM,
            h_space: 0,
            align_h: ALIGN.CENTER_H,
            show_level: SHOW_NORMAL
          })
          safeCreate(W.IMG, {
            x: gx + 36,
            y: gy + 88,
            src: 'icons/lbl_steps.png',
            show_level: SHOW_NORMAL
          })
        }
        break
      }

      case EDIT_TYPE.SPO2: {
        safeCreate(W.IMG, {
          x: gx,
          y: gy,
          src: 'rings/generic.png',
          show_level: SHOW_NORMAL
        })
        safeCreate(W.IMG, {
          x: gx + 49,
          y: gy + 15,
          src: 'icons/spo2.png',
          show_level: SHOW_NORMAL
        })
        this.createLowPowerAnim({
          x: gx + 14,
          y: gy + 41,
          anim_path: 'anim/spo2',
          anim_prefix: 'spo2',
          anim_size: 12,
          default_frame_index: 0
        })
        safeCreate(W.TEXT_IMG, {
          x: gx + 14,
          y: gy + 72,
          w: 96,
          h: 26,
          type: DATA_TYPE.SPO2,
          font_array: FONT_MD,
          unit_sc: 'fonts/md/pct.png',
          unit_tc: 'fonts/md/pct.png',
          unit_en: 'fonts/md/pct.png',
          h_space: 1,
          align_h: ALIGN.CENTER_H,
          show_level: SHOW_NORMAL
        })
        safeCreate(W.IMG, {
          x: gx + 36,
          y: gy + 98,
          src: 'icons/lbl_spo2.png',
          show_level: SHOW_NORMAL
        })
        break
      }

      case EDIT_TYPE.STRESS: {
        safeCreate(W.IMG, {
          x: gx,
          y: gy,
          src: 'rings/generic.png',
          show_level: SHOW_NORMAL
        })
        safeCreate(W.IMG, {
          x: gx + 49,
          y: gy + 15,
          src: 'icons/stress.png',
          show_level: SHOW_NORMAL
        })
        this.createLowPowerAnim({
          x: gx + 14,
          y: gy + 42,
          anim_path: 'anim/stress',
          anim_prefix: 'stress',
          anim_size: 12,
          default_frame_index: 0
        })
        safeCreate(W.TEXT_IMG, {
          x: gx + 16,
          y: gy + 72,
          w: 92,
          h: 26,
          type: DATA_TYPE.STRESS,
          font_array: FONT_MD,
          h_space: 1,
          align_h: ALIGN.CENTER_H,
          show_level: SHOW_NORMAL
        })
        safeCreate(W.IMG, {
          x: gx + 36,
          y: gy + 98,
          src: 'icons/lbl_stress.png',
          show_level: SHOW_NORMAL
        })
        break
      }

      case EDIT_TYPE.CAL: {
        safeCreate(W.IMG, {
          x: gx,
          y: gy,
          src: 'rings/generic.png',
          show_level: SHOW_NORMAL
        })
        this.createLowPowerAnim({
          x: gx + 45,
          y: gy + 20,
          anim_path: 'anim/cal',
          anim_prefix: 'cal',
          anim_size: 12,
          default_frame_index: 0
        })
        safeCreate(W.TEXT_IMG, {
          x: gx + 14,
          y: gy + 60,
          w: 96,
          h: 26,
          type: DATA_TYPE.CAL,
          font_array: FONT_MD,
          h_space: 1,
          align_h: ALIGN.CENTER_H,
          show_level: SHOW_NORMAL
        })
        safeCreate(W.IMG, {
          x: gx + 36,
          y: gy + 90,
          src: 'icons/lbl_kcal.png',
          show_level: SHOW_NORMAL
        })
        break
      }

      case EDIT_TYPE.WEATHER_CURRENT: {
        safeCreate(W.IMG, {
          x: gx,
          y: gy,
          src: 'rings/generic.png',
          show_level: SHOW_NORMAL
        })
        safeCreate(W.IMG, {
          x: gx + 47,
          y: gy + 24,
          src: 'icons/weather.png',
          show_level: SHOW_NORMAL
        })
        safeCreate(W.TEXT_IMG, {
          x: gx + 14,
          y: gy + 58,
          w: 96,
          h: 26,
          type: DATA_TYPE.WEATHER_CURRENT,
          font_array: FONT_MD,
          negative_image: 'fonts/md/minus.png',
          unit_sc: 'fonts/md/degc.png',
          unit_tc: 'fonts/md/degc.png',
          unit_en: 'fonts/md/degc.png',
          h_space: 1,
          align_h: ALIGN.CENTER_H,
          show_level: SHOW_NORMAL
        })
        safeCreate(W.IMG, {
          x: gx + 36,
          y: gy + 90,
          src: 'icons/lbl_temp.png',
          show_level: SHOW_NORMAL
        })
        break
      }

      case EDIT_TYPE.DISTANCE: {
        safeCreate(W.IMG, {
          x: gx,
          y: gy,
          src: 'rings/generic.png',
          show_level: SHOW_NORMAL
        })
        safeCreate(W.IMG, {
          x: gx + 49,
          y: gy + 24,
          src: 'icons/distance.png',
          show_level: SHOW_NORMAL
        })
        safeCreate(W.TEXT_IMG, {
          x: gx + 14,
          y: gy + 58,
          w: 96,
          h: 26,
          type: DATA_TYPE.DISTANCE,
          font_array: FONT_MD,
          dot_image: 'fonts/md/dot.png',
          h_space: 1,
          align_h: ALIGN.CENTER_H,
          show_level: SHOW_NORMAL
        })
        safeCreate(W.IMG, {
          x: gx + 36,
          y: gy + 90,
          src: 'icons/lbl_km.png',
          show_level: SHOW_NORMAL
        })
        break
      }

      case EDIT_TYPE.STAND: {
        safeCreate(W.IMG, {
          x: gx,
          y: gy,
          src: 'rings/generic.png',
          show_level: SHOW_NORMAL
        })
        safeCreate(W.IMG, {
          x: gx + 49,
          y: gy + 24,
          src: 'icons/stand.png',
          show_level: SHOW_NORMAL
        })
        safeCreate(W.TEXT_IMG, {
          x: gx + 16,
          y: gy + 58,
          w: 92,
          h: 26,
          type: DATA_TYPE.STAND,
          font_array: FONT_MD,
          h_space: 1,
          align_h: ALIGN.CENTER_H,
          show_level: SHOW_NORMAL
        })
        safeCreate(W.IMG, {
          x: gx + 36,
          y: gy + 90,
          src: 'icons/lbl_stand.png',
          show_level: SHOW_NORMAL
        })
        break
      }
    }
  },

  /**
   * Render the heavy 112x68 Bottom-Right tactical box complication (x: 302, y: 314).
   */
  drawBoxComplication(bx, by, editType) {
    const SHOW_NORMAL = SHOW_LEVEL.ONLY_NORMAL

    switch (editType) {
      case EDIT_TYPE.DATE: {
        safeCreate(W.IMG_DATE, {
          month_startX: bx + 13,
          month_startY: by + 12,
          month_unit_sc: 'fonts/sm/month.png',
          month_unit_tc: 'fonts/sm/month.png',
          month_unit_en: 'fonts/sm/month.png',
          month_align: ALIGN.LEFT,
          month_space: 0,
          month_zero: 0,
          month_en_array: FONT_SM,
          month_sc_array: FONT_SM,
          month_tc_array: FONT_SM,
          day_follow: 1,
          day_unit_sc: 'fonts/sm/day.png',
          day_unit_tc: 'fonts/sm/day.png',
          day_unit_en: 'fonts/sm/day.png',
          day_space: 0,
          day_zero: 0,
          day_en_array: FONT_SM,
          day_sc_array: FONT_SM,
          day_tc_array: FONT_SM,
          show_level: SHOW_NORMAL
        })
        safeCreate(W.IMG_WEEK, {
          x: bx + 30,
          y: by + 36,
          week_en: WEEK_EN,
          week_tc: WEEK_TC,
          week_sc: WEEK_SC,
          show_level: SHOW_NORMAL
        })
        break
      }

      case CUSTOM_TYPE_DIGITAL_TIME: {
        safeCreate(W.IMG, {
          x: bx + 30,
          y: by + 11,
          src: 'icons/lbl_time.png',
          show_level: SHOW_NORMAL
        })
        safeCreate(W.IMG_TIME, {
          hour_zero: 1,
          hour_startX: bx + 15,
          hour_startY: by + 30,
          hour_array: FONT_MD,
          hour_space: 1,
          hour_unit_sc: 'fonts/md/colon.png',
          hour_unit_tc: 'fonts/md/colon.png',
          hour_unit_en: 'fonts/md/colon.png',
          hour_align: ALIGN.LEFT,
          minute_zero: 1,
          minute_follow: 1,
          minute_array: FONT_MD,
          minute_space: 1,
          show_level: SHOW_NORMAL
        })
        break
      }

      case EDIT_TYPE.WEATHER_CURRENT: {
        safeCreate(W.IMG, {
          x: bx + 41,
          y: by + 10,
          src: 'icons/weather.png',
          show_level: SHOW_NORMAL
        })
        safeCreate(W.TEXT_IMG, {
          x: bx + 10,
          y: by + 36,
          w: 92,
          h: 26,
          type: DATA_TYPE.WEATHER_CURRENT,
          font_array: FONT_MD,
          negative_image: 'fonts/md/minus.png',
          unit_sc: 'fonts/md/degc.png',
          unit_tc: 'fonts/md/degc.png',
          unit_en: 'fonts/md/degc.png',
          h_space: 1,
          align_h: ALIGN.CENTER_H,
          show_level: SHOW_NORMAL
        })
        break
      }

      case EDIT_TYPE.BATTERY: {
        safeCreate(W.IMG, {
          x: bx + 30,
          y: by + 11,
          src: 'icons/lbl_bat.png',
          show_level: SHOW_NORMAL
        })
        safeCreate(W.TEXT_IMG, {
          x: bx + 10,
          y: by + 32,
          w: 92,
          h: 26,
          type: DATA_TYPE.BATTERY,
          font_array: FONT_MD,
          unit_sc: 'fonts/md/pct.png',
          unit_tc: 'fonts/md/pct.png',
          unit_en: 'fonts/md/pct.png',
          h_space: 1,
          align_h: ALIGN.CENTER_H,
          show_level: SHOW_NORMAL
        })
        break
      }

      case EDIT_TYPE.HEART: {
        safeCreate(W.IMG, {
          x: bx + 30,
          y: by + 11,
          src: 'icons/lbl_bpm.png',
          show_level: SHOW_NORMAL
        })
        safeCreate(W.TEXT_IMG, {
          x: bx + 12,
          y: by + 32,
          w: 88,
          h: 26,
          type: DATA_TYPE.HEART,
          font_array: FONT_MD,
          h_space: 1,
          align_h: ALIGN.CENTER_H,
          show_level: SHOW_NORMAL
        })
        break
      }

      case EDIT_TYPE.SPO2: {
        safeCreate(W.IMG, {
          x: bx + 30,
          y: by + 11,
          src: 'icons/lbl_spo2.png',
          show_level: SHOW_NORMAL
        })
        safeCreate(W.TEXT_IMG, {
          x: bx + 10,
          y: by + 32,
          w: 92,
          h: 26,
          type: DATA_TYPE.SPO2,
          font_array: FONT_MD,
          unit_sc: 'fonts/md/pct.png',
          unit_tc: 'fonts/md/pct.png',
          unit_en: 'fonts/md/pct.png',
          h_space: 1,
          align_h: ALIGN.CENTER_H,
          show_level: SHOW_NORMAL
        })
        break
      }
    }
  },

  init_view() {
    // 1. Background
    safeCreate(W.IMG, {
      x: 0,
      y: 0,
      w: 480,
      h: 480,
      src: 'bg.png',
      show_level: SHOW_LEVEL.ONLY_NORMAL | SHOW_LEVEL.ONLY_EDIT
    })

    // 2. Four Customizable Complication Zones
    const leftRightOptions = [
      { type: EDIT_TYPE.HEART, preview: 'edit/prev_heart.png' },
      { type: EDIT_TYPE.BATTERY, preview: 'edit/prev_bat.png' },
      { type: EDIT_TYPE.SPO2, preview: 'edit/prev_spo2.png' },
      { type: EDIT_TYPE.STRESS, preview: 'edit/prev_stress.png' },
      { type: EDIT_TYPE.STEP, preview: 'edit/prev_step.png' },
      { type: EDIT_TYPE.CAL, preview: 'edit/prev_cal.png' }
    ]

    const bottomOptions = [
      { type: EDIT_TYPE.STEP, preview: 'edit/prev_step.png' },
      { type: EDIT_TYPE.WEATHER_CURRENT, preview: 'edit/prev_weather.png' },
      { type: EDIT_TYPE.CAL, preview: 'edit/prev_cal.png' },
      { type: EDIT_TYPE.DISTANCE, preview: 'edit/prev_distance.png' },
      { type: EDIT_TYPE.HEART, preview: 'edit/prev_heart.png' },
      { type: EDIT_TYPE.STAND, preview: 'edit/prev_stand.png' },
      { type: EDIT_TYPE.SPO2, preview: 'edit/prev_spo2.png' }
    ]

    const boxOptions = [
      { type: EDIT_TYPE.DATE, preview: 'edit/prev_box_date.png' },
      {
        type: CUSTOM_TYPE_DIGITAL_TIME,
        preview: 'edit/prev_box_time.png',
        title_sc: '数字时间',
        title_tc: '數位時間',
        title_en: 'Digital Time'
      },
      { type: EDIT_TYPE.WEATHER_CURRENT, preview: 'edit/prev_box_weather.png' },
      { type: EDIT_TYPE.BATTERY, preview: 'edit/prev_box_bat.png' },
      { type: EDIT_TYPE.HEART, preview: 'edit/prev_box_heart.png' },
      { type: EDIT_TYPE.SPO2, preview: 'edit/prev_box_spo2.png' }
    ]

    const editLeft = safeCreate(W.WATCHFACE_EDIT_GROUP, {
      edit_id: 101,
      x: 70,
      y: 178,
      w: 124,
      h: 124,
      select_image: 'edit/select_circle.png',
      un_select_image: 'edit/unselect_circle.png',
      default_type: EDIT_TYPE.HEART,
      optional_types: leftRightOptions,
      count: leftRightOptions.length,
      tips_BG: 'edit/tips_bg.png',
      tips_x: -3,
      tips_y: -42,
      tips_width: 130
    })

    const editRight = safeCreate(W.WATCHFACE_EDIT_GROUP, {
      edit_id: 102,
      x: 286,
      y: 178,
      w: 124,
      h: 124,
      select_image: 'edit/select_circle.png',
      un_select_image: 'edit/unselect_circle.png',
      default_type: EDIT_TYPE.BATTERY,
      optional_types: leftRightOptions,
      count: leftRightOptions.length,
      tips_BG: 'edit/tips_bg.png',
      tips_x: -3,
      tips_y: -42,
      tips_width: 130
    })

    const editBottom = safeCreate(W.WATCHFACE_EDIT_GROUP, {
      edit_id: 103,
      x: 178,
      y: 286,
      w: 124,
      h: 124,
      select_image: 'edit/select_circle.png',
      un_select_image: 'edit/unselect_circle.png',
      default_type: EDIT_TYPE.STEP,
      optional_types: bottomOptions,
      count: bottomOptions.length,
      tips_BG: 'edit/tips_bg.png',
      tips_x: -3,
      tips_y: -42,
      tips_width: 130
    })

    const editBox = safeCreate(W.WATCHFACE_EDIT_GROUP, {
      edit_id: 104,
      x: 302,
      y: 314,
      w: 112,
      h: 68,
      select_image: 'edit/select_box.png',
      un_select_image: 'edit/unselect_box.png',
      default_type: EDIT_TYPE.DATE,
      optional_types: boxOptions,
      count: boxOptions.length,
      tips_BG: 'edit/tips_bg.png',
      tips_x: -9,
      tips_y: -42,
      tips_width: 130
    })

    const getEditType = (grp, fallback) => {
      try {
        if (grp) {
          const t = grp.getProperty(PROP.CURRENT_TYPE)
          if (t !== undefined && t !== null) return t
        }
      } catch (e) {}
      return fallback
    }

    this.drawCircleComplication(70, 178, getEditType(editLeft, EDIT_TYPE.HEART), false)
    this.drawCircleComplication(286, 178, getEditType(editRight, EDIT_TYPE.BATTERY), false)
    this.drawCircleComplication(178, 286, getEditType(editBottom, EDIT_TYPE.STEP), true)
    this.drawBoxComplication(302, 314, getEditType(editBox, EDIT_TYPE.DATE))

    // 3. Chunky Rugged Analog Hands
    safeCreate(W.TIME_POINTER, {
      hour_centerX: 240,
      hour_centerY: 240,
      hour_posX: 23,
      hour_posY: 120,
      hour_path: 'hands/hour.png',
      minute_centerX: 240,
      minute_centerY: 240,
      minute_posX: 20,
      minute_posY: 174,
      minute_path: 'hands/minute.png',
      second_centerX: 240,
      second_centerY: 240,
      second_posX: 22,
      second_posY: 194,
      second_path: 'hands/second.png',
      second_cover_path: 'hands/cover.png',
      second_cover_x: 225,
      second_cover_y: 225,
      show_level: SHOW_LEVEL.ONLY_NORMAL
    })

    // 4. Edit Mode Overlay Masks
    safeCreate(W.WATCHFACE_EDIT_MASK, {
      x: 0,
      y: 0,
      w: 480,
      h: 480,
      src: 'edit/mask_100.png',
      show_level: SHOW_LEVEL.ONLY_EDIT
    })

    safeCreate(W.WATCHFACE_EDIT_FG_MASK, {
      x: 0,
      y: 0,
      w: 480,
      h: 480,
      src: 'edit/mask_70.png',
      show_level: SHOW_LEVEL.ONLY_EDIT
    })

    // 5. Lifecycle Power Management
    safeCreate(W.WIDGET_DELEGATE, {
      resume_call: () => {
        this.startAllAnimations()
      },
      pause_call: () => {
        this.stopAllAnimations()
      }
    })
  }
})
